import java.io.*;
import java.util.*;

public class Main {
    static int bestProfit(int k, int[] prices) {
        //@ table
        int n = prices.length;
        int[][] profit = new int[k + 1][n];
        //@ trade
        for (int t = 1; t <= k; t++) {
            int bought = -prices[0];
            //@ day
            for (int d = 1; d < n; d++) {
                //@ sell
                profit[t][d] = Math.max(profit[t][d - 1], bought + prices[d]);
                //@ buy
                bought = Math.max(bought, profit[t - 1][d] - prices[d]);
            //@ -
            }
        }
        //@ done
        return profit[k][n - 1];
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int k = Integer.parseInt(in.readLine().trim());
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] prices = new int[n];
        for (int i = 0; i < n; i++) prices[i] = Integer.parseInt(tokens.nextToken());
        System.out.println(bestProfit(k, prices));
    //@ -
    }
}
