import java.io.*;
import java.util.*;

public class Main {
    static int knapsack(int capacity, int[] weight, int[] value) {
        //@ start
        int n = weight.length;
        int[][] best = new int[n + 1][capacity + 1];
        //@ item
        for (int i = 1; i <= n; i++) {
            int w = weight[i - 1], v = value[i - 1];
            //@ room
            for (int c = 0; c <= capacity; c++) {
                //@ leave
                best[i][c] = best[i - 1][c];
                //@ take
                if (w <= c) {
                    best[i][c] = Math.max(best[i][c], best[i - 1][c - w] + v);
                }
            //@ -
            }
        }
        //@ done
        return best[n][capacity];
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int capacity = Integer.parseInt(in.readLine().trim());
        int n = Integer.parseInt(in.readLine().trim());
        int[] weight = new int[n], value = new int[n];
        for (int i = 0; i < n; i++) {
            StringTokenizer tokens = new StringTokenizer(in.readLine());
            weight[i] = Integer.parseInt(tokens.nextToken());
            value[i] = Integer.parseInt(tokens.nextToken());
        }
        System.out.println(knapsack(capacity, weight, value));
    //@ -
    }
}
