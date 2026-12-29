import java.io.*;
import java.util.*;

public class Main {
    static StreamTokenizer in = new StreamTokenizer(new InputStreamReader(System.in));

    static int next() throws IOException {
        in.nextToken();
        return (int) in.nval;
    }

    static List<int[]> skyline(int[][] buildings) {
        //@ sort
        Arrays.sort(buildings, (a, b) -> Integer.compare(a[0], b[0]));
        int[] edges = new int[2 * buildings.length];
        for (int i = 0; i < buildings.length; i++) {
            edges[2 * i] = buildings[i][0];
            edges[2 * i + 1] = buildings[i][1];
        }
        Arrays.sort(edges);
        // The tallest building is on top.
        PriorityQueue<int[]> open = new PriorityQueue<>(
                (a, b) -> Integer.compare(b[2], a[2]));
        List<int[]> out = new ArrayList<>();
        int next = 0, before = 0;
        for (int x : edges) {
            //@ begin
            while (next < buildings.length && buildings[next][0] <= x) {
                open.add(buildings[next]);
                next++;
            }
            //@ over
            while (!open.isEmpty() && open.peek()[1] <= x) open.poll();
            //@ report
            int height = open.isEmpty() ? 0 : open.peek()[2];
            if (height != before) {
                out.add(new int[]{x, height});
                before = height;
            }
        //@ -
        }
        //@ done
        return out;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        int[][] buildings = new int[next()][3];
        for (int[] building : buildings) {
            for (int k = 0; k < 3; k++) building[k] = next();
        }
        StringBuilder out = new StringBuilder();
        for (int[] pair : skyline(buildings)) {
            out.append(pair[0]).append(" ").append(pair[1]).append("\n");
        }
        System.out.print(out);
    //@ -
    }
}
