import java.io.*;
import java.util.*;

public class Main {
    static StreamTokenizer in = new StreamTokenizer(new InputStreamReader(System.in));

    static int next() throws IOException {
        in.nextToken();
        return (int) in.nval;
    }

    static int cheapest(int n, int[][] flights, int src, int dst, int k) {
        //@ start
        final int NEVER = 1_000_000_000;
        int[] cost = new int[n];
        Arrays.fill(cost, NEVER);
        cost[src] = 0;
        //@ round
        for (int flight = 1; flight <= k + 1; flight++) {
            int[] next = cost.clone();
            //@ fly
            for (int[] f : flights) {
                next[f[1]] = Math.min(next[f[1]], cost[f[0]] + f[2]);
            }
            //@ finish
            cost = next;
        //@ -
        }
        //@ done
        return cost[dst] < NEVER ? cost[dst] : -1;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        int n = next(), m = next();
        int[][] flights = new int[m][3];
        for (int[] edge : flights) {
            for (int k = 0; k < 3; k++) edge[k] = next();
        }
        System.out.println(cheapest(n, flights, next(), next(), next()));
    //@ -
    }
}
