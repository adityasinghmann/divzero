import java.io.*;
import java.util.*;

public class Main {
    static StreamTokenizer in = new StreamTokenizer(new InputStreamReader(System.in));

    static int next() throws IOException {
        in.nextToken();
        return (int) in.nval;
    }

    static List<int[]> closest(int[][] points, int k) {
        //@ start
        PriorityQueue<int[]> heap = new PriorityQueue<>((a, b) -> {
            if (a[0] != b[0]) return b[0] - a[0];
            return a[1] != b[1] ? b[1] - a[1] : b[2] - a[2];
        });
        for (int[] p : points) {
            //@ add
            heap.add(new int[]{p[0] * p[0] + p[1] * p[1], p[0], p[1]});
            //@ drop
            if (heap.size() > k) heap.poll();
        //@ -
        }
        //@ empty
        List<int[]> out = new ArrayList<>();
        while (!heap.isEmpty()) out.add(heap.poll());
        //@ turn
        Collections.reverse(out);
        return out;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        int[][] points = new int[next()][2];
        for (int[] p : points) {
            p[0] = next();
            p[1] = next();
        }
        StringBuilder out = new StringBuilder();
        for (int[] p : closest(points, next())) {
            out.append(p[1]).append(" ").append(p[2]).append("\n");
        }
        System.out.print(out);
    //@ -
    }
}
