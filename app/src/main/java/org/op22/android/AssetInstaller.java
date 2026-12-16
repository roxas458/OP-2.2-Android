package org.op22.android;

import android.content.ContentResolver;
import android.database.Cursor;
import android.net.Uri;
import android.provider.DocumentsContract;
import java.io.*;
import java.util.*;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.concurrent.CancellationException;

/** Imports selected data only; never edits the source or replaces installed files. */
final class AssetInstaller {
    private static final String DIR = DocumentsContract.Document.MIME_TYPE_DIR;
    private static final String[] COLS = {
        DocumentsContract.Document.COLUMN_DOCUMENT_ID, DocumentsContract.Document.COLUMN_DISPLAY_NAME,
        DocumentsContract.Document.COLUMN_MIME_TYPE
    };
    private static final Set<String> DATA_DIRS = new HashSet<>(Arrays.asList("gamedata", "db", "patches", "mods"));
    private final ContentResolver resolver;
    private final Uri tree;
    private final Set<String> visited = new HashSet<>();
    private int count;
    AssetInstaller(ContentResolver resolver, Uri tree) { this.resolver = resolver; this.tree = tree; }
    private static final class Entry {
        final String id, name; final boolean directory;
        Entry(String id, String name, boolean directory) { this.id=id; this.name=name; this.directory=directory; }
    }
    private List<Entry> children(String id) throws IOException {
        if (!visited.add(id)) throw new IOException("Repeated directory ID");
        Uri uri=DocumentsContract.buildChildDocumentsUriUsingTree(tree,id);
        List<Entry> entries=new ArrayList<>();
        Set<String> names=new HashSet<>();
        try (Cursor c=resolver.query(uri,COLS,null,null,null)) {
            if(c==null) throw new IOException("Cannot read selected directory");
            while(c.moveToNext()) {
                checkCancelled();
                String key=c.getString(0), name=c.getString(1);
                if(key==null || name==null || name.isEmpty() || name.equals(".") || name.equals("..") ||
                    name.indexOf('/')>=0 || name.indexOf('\\')>=0 || name.indexOf('\0')>=0)
                    throw new IOException("Invalid document name");
                if(!names.add(name.toLowerCase(Locale.ROOT))) throw new IOException("Ambiguous names: "+name);
                if(++count>250000) throw new IOException("Too many entries");
                entries.add(new Entry(key,name,DIR.equals(c.getString(2))));
            }
        }
        return entries;
    }
    private static void checkCancelled() { if(Thread.currentThread().isInterrupted()) throw new CancellationException(); }
    private static boolean archive(String name) { return name.matches(".*\\.(db[0-9a-z_]*|xdb|sq[0-9a-z_]*)"); }
    private InputStream open(Entry e) throws IOException {
        InputStream input=resolver.openInputStream(DocumentsContract.buildDocumentUriUsingTree(tree,e.id));
        if(input==null) throw new IOException("Cannot open "+e.name);
        return input;
    }
    private void copy(Entry e, Path target, int depth) throws IOException {
        checkCancelled();
        if(depth>64) throw new IOException("Directory nesting too deep");
        if(e.directory) {
            Files.createDirectory(target);
            for(Entry child:children(e.id)) copy(child,target.resolve(child.name),depth+1);
        } else {
            try(InputStream in=open(e); OutputStream out=Files.newOutputStream(target,java.nio.file.StandardOpenOption.CREATE_NEW,java.nio.file.StandardOpenOption.WRITE)) {
                byte[] buffer=new byte[128*1024]; int n;
                while((n=in.read(buffer))!=-1) { checkCancelled(); out.write(buffer,0,n); }
            }
        }
    }
    private static void deleteTree(Path path) throws IOException {
        if(!Files.exists(path,java.nio.file.LinkOption.NOFOLLOW_LINKS)) return;
        try(java.util.stream.Stream<Path> stream=Files.walk(path)) {
            Iterator<Path> it=stream.sorted(Comparator.reverseOrder()).iterator();
            while(it.hasNext()) Files.deleteIfExists(it.next());
        }
    }
    String install(File rootFile) throws IOException {
        if(rootFile==null) throw new IOException("App storage unavailable");
        Path root=rootFile.toPath();
        List<Entry> entries=children(DocumentsContract.getTreeDocumentId(tree));
        Entry config=null; List<Entry> assets=new ArrayList<>();
        for(Entry e:entries) {
            String name=e.name.toLowerCase(Locale.ROOT);
            if(!e.directory && name.equals("fsgame.ltx")) config=e;
            else if((e.directory && DATA_DIRS.contains(name)) || (!e.directory && archive(name))) assets.add(e);
        }
        if(config==null || assets.isEmpty()) throw new IOException("Select the root with fsgame.ltx and game archives/data");
        List<Path> targets=new ArrayList<>();
        for(Entry e:assets) targets.add(root.resolve(e.directory?e.name.toLowerCase(Locale.ROOT):e.name));
        Path cfg=root.resolve("fsgame.ltx");
        targets.add(cfg);
        for(Path target:targets) if(Files.exists(target,java.nio.file.LinkOption.NOFOLLOW_LINKS))
            throw new IOException("Existing data will not be overwritten: "+target.getFileName());
        Path staging=Files.createTempDirectory(root,".op22-import-");
        List<Path> moved=new ArrayList<>();
        try {
            for(int i=0;i<assets.size();i++) copy(assets.get(i),staging.resolve(targets.get(i).getFileName()),0);
            byte[] data;
            try(InputStream in=open(config); ByteArrayOutputStream out=new ByteArrayOutputStream()) {
                byte[] b=new byte[8192]; int n;
                while((n=in.read(b))!=-1) { if(out.size()+n>1024*1024) throw new IOException("Config too large"); out.write(b,0,n); }
                data=AssetProfile.adapt(out.toByteArray());
            }
            Files.write(staging.resolve("fsgame.ltx"),data,java.nio.file.StandardOpenOption.CREATE_NEW,java.nio.file.StandardOpenOption.WRITE);
            // Publish config last; a partial copy never creates a launch-ready config.
            for(Path target:targets) {
                checkCancelled();
                Files.move(staging.resolve(target.getFileName()),target);
                moved.add(target);
            }
            return "Imported "+assets.size()+" root entries. fsgame.ltx prepared; archive compatibility not verified.";
        } catch(IOException | RuntimeException e) {
            for(Path target:moved) try { deleteTree(target); } catch(IOException cleanup) { e.addSuppressed(cleanup); }
            throw e;
        } finally { deleteTree(staging); }
    }
}
