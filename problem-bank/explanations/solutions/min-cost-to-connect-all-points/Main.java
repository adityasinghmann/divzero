import java.io.*;
import java.util.*;

public class Main {
    static StreamTokenizer in = new StreamTokenizer(new InputStreamReader(System.in));

    static int next() throws IOException {
        in.nextToken();
        return (int) in.nval;
    }

    static int connectAll(int[][] points) {
        //@ start
        int n = points.length, total = 0;
        int[] cost = new int[n];
        boolean[] inside = new boolean[n];
        Arrays.fill(cost, Integer.MAX_VALUE);
        cost[0] = 0;
        for (int round = 0; round < n; round++) {
            //@ pick
            int p = -1;
            for (int q = 0; q < n; q++) {
                if (!inside[q] && (p == -1 || cost[q] < cost[p])) p = q;
            }
            inside[p] = true;
            total += cost[p];
            //@ update
            for (int q = 0; q < n; q++) {
                int dx = Math.abs(points[p][0] - points[q][0]);
                int dy = Math.abs(points[p][1] - points[q][1]);
                if (!inside[q]) cost[q] = Math.min(cost[q], dx + dy);
            }
        //@ -
        }
        //@ done
        return total;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        int n = next();
        int[][] points = new int[n][2];
        for (int[] point : points) {
            point[0] = next();
            point[1] = next();
        }
        System.out.println(connectAll(points));
    //@ -
    }
}
