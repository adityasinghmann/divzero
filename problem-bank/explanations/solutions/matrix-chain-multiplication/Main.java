import java.io.*;
import java.util.*;

public class Main {
    static int cheapestOrder(int[] dims) {
        //@ single
        int n = dims.length - 1;
        int[][] cost = new int[n][n];
        //@ piece
        for (int length = 2; length <= n; length++) {
            for (int i = 0; i + length <= n; i++) {
                int j = i + length - 1;
                cost[i][j] = 1000000000;
                //@ split
                for (int k = i; k < j; k++) {
                    int join = dims[i] * dims[k + 1] * dims[j + 1];
                    int total = cost[i][k] + cost[k + 1][j] + join;
                    cost[i][j] = Math.min(cost[i][j], total);
                }
            //@ -
            }
        }
        //@ done
        return cost[0][n - 1];
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] dims = new int[n];
        for (int i = 0; i < n; i++) dims[i] = Integer.parseInt(tokens.nextToken());
        System.out.println(cheapestOrder(dims));
    //@ -
    }
}
