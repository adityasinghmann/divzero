import java.io.*;
import java.util.*;

public class Main {
    static Map<Integer, Integer> value = new HashMap<>(), uses = new HashMap<>();
    // Number of uses -> keys. A LinkedHashSet keeps their order, the oldest first.
    static Map<Integer, LinkedHashSet<Integer>> group = new HashMap<>();
    static int least = 0;

    static void touch(int key) {
        //@ touch
        int count = uses.get(key);
        uses.put(key, count + 1);
        group.get(count).remove(key);
        if (group.get(count).isEmpty() && least == count) least++;
        group.computeIfAbsent(count + 1, c -> new LinkedHashSet<>()).add(key);
    //@ -
    }

    static List<Integer> run(int capacity, int[][] ops) {
        //@ start
        List<Integer> out = new ArrayList<>();
        for (int[] op : ops) {
            boolean isGet = op[0] == 0, known = value.containsKey(op[1]);
            int key = op[1], x = op[2];
            //@ absent
            if (isGet && !known) {
                out.add(-1);
            //@ get
            } else if (isGet) {
                out.add(value.get(key));
                touch(key);
            //@ change
            } else if (known) {
                value.put(key, x);
                touch(key);
            //@ -
            } else {
                //@ evict
                if (value.size() == capacity) {
                    int oldest = group.get(least).iterator().next();
                    group.get(least).remove(oldest);
                    value.remove(oldest);
                    uses.remove(oldest);
                }
                //@ insert
                value.put(key, x);
                uses.put(key, 1);
                group.computeIfAbsent(1, c -> new LinkedHashSet<>()).add(key);
                least = 1;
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
