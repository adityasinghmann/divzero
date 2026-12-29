import java.io.*;
import java.util.*;

public class Main {
    static StreamTokenizer in = new StreamTokenizer(new InputStreamReader(System.in));

    static int next() throws IOException {
        in.nextToken();
        return (int) in.nval;
    }

    static List<Integer> merge(int[][] lists) {
        //@ start
        PriorityQueue<int[]> heap =
                new PriorityQueue<>((a, b) -> Integer.compare(a[0], b[0]));
        for (int i = 0; i < lists.length; i++) {
            if (lists[i].length > 0) heap.add(new int[]{lists[i][0], i, 0});
        }
        List<Integer> out = new ArrayList<>();
        while (!heap.isEmpty()) {
            //@ take
            int[] top = heap.poll();
            int i = top[1], place = top[2];
            out.add(top[0]);
            //@ next
            if (place + 1 < lists[i].length) {
                heap.add(new int[]{lists[i][place + 1], i, place + 1});
            }
        //@ -
        }
        //@ done
        return out;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        int[][] lists = new int[next()][];
        for (int i = 0; i < lists.length; i++) {
            lists[i] = new int[next()];
            for (int j = 0; j < lists[i].length; j++) lists[i][j] = next();
        }
        List<Integer> all = merge(lists);
        StringBuilder out = new StringBuilder(all.isEmpty() ? "EMPTY" : "");
        for (int x : all) out.append(x).append(" ");
        System.out.println(out);
    //@ -
    }
}
