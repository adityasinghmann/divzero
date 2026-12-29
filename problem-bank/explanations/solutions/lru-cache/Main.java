import java.io.*;
import java.util.*;

public class Main {
    static class Entry {
        int value, older, newer;  // older and newer are keys

        Entry(int value, int older, int newer) {
            this.value = value;
            this.older = older;
            this.newer = newer;
        }
    }

    static final int OLD = -1, NEW = -2;  // the two ends of the list

    static void unlink(Map<Integer, Entry> cache, int key) {
        //@ unlink
        Entry entry = cache.get(key);
        cache.get(entry.older).newer = entry.newer;
        cache.get(entry.newer).older = entry.older;
    //@ -
    }

    static void append(Map<Integer, Entry> cache, int key, int value) {
        //@ append
        int last = cache.get(NEW).older;
        cache.put(key, new Entry(value, last, NEW));
        cache.get(last).newer = key;
        cache.get(NEW).older = key;
    //@ -
    }

    static List<Integer> run(int capacity, int[][] ops) {
        //@ start
        Map<Integer, Entry> cache = new HashMap<>();
        cache.put(OLD, new Entry(0, OLD, NEW));
        cache.put(NEW, new Entry(0, OLD, NEW));
        List<Integer> out = new ArrayList<>();
        for (int[] op : ops) {
            int key = op[1], value = op[2];
            boolean known = cache.containsKey(key);
            if (op[0] == 0) {
                //@ get
                if (known) {
                    value = cache.get(key).value;
                    unlink(cache, key);
                    append(cache, key, value);
                    out.add(value);
                //@ absent
                } else {
                    out.add(-1);
                }
            //@ -
            } else {
                //@ put
                if (known) unlink(cache, key);
                append(cache, key, value);
                //@ evict
                if (cache.size() > capacity + 2) {
                    int oldest = cache.get(OLD).newer;
                    unlink(cache, oldest);
                    cache.remove(oldest);
                }
            //@ -
            }
        }
        //@ done
        return out;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int capacity = Integer.parseInt(in.readLine().trim());
        int[][] ops = new int[Integer.parseInt(in.readLine().trim())][3];
        for (int[] op : ops) {
            String[] parts = in.readLine().trim().split(" ");
            op[0] = parts[0].equals("get") ? 0 : 1;
            op[1] = Integer.parseInt(parts[1]);
            if (op[0] == 1) op[2] = Integer.parseInt(parts[2]);
        }
        StringBuilder out = new StringBuilder();
        for (int answer : run(capacity, ops)) out.append(answer).append("\n");
        System.out.print(out);
    //@ -
    }
}
