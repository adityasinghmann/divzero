import java.io.*;
import java.util.*;

public class Main {
    static StreamTokenizer in = new StreamTokenizer(new InputStreamReader(System.in));

    static int next() throws IOException {
        in.nextToken();
        return (int) in.nval;
    }

    static boolean negativeCycle(int n, int[][] edges) {
        //@ start
        long[] cost = new long[n + 1];
        //@ round
        for (int round = 1; round <= n; round++) {
            boolean changed = false;
            //@ relax
            for (int[] edge : edges) {
                int u = edge[0], v = edge[1], w = edge[2];
                if (cost[u] + w < cost[v]) {
                    cost[v] = cost[u] + w;
                    changed = true;
                }
            }
            //@ calm
            if (!changed) return false;
        //@ -
        }
        //@ done
        return true;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        int n = next(), m = next();
        int[][] edges = new int[m][3];
        for (int[] edge : edges) {
            for (int k = 0; k < 3; k++) edge[k] = next();
        }
        System.out.println(negativeCycle(n, edges));
    //@ -
    }
}
