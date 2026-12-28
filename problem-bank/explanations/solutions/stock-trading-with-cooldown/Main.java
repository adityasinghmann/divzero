import java.io.*;
import java.util.*;

public class Main {
    static int bestProfit(int[] prices) {
        //@ first
        final int IMPOSSIBLE = -1000000000;
        int n = prices.length;
        int[] hold = new int[n], sold = new int[n], rest = new int[n];
        hold[0] = -prices[0];
        sold[0] = IMPOSSIBLE;
        rest[0] = 0;
        //@ day
        for (int d = 1; d < n; d++) {
            //@ hold
            hold[d] = Math.max(hold[d - 1], rest[d - 1] - prices[d]);
            //@ sold
            sold[d] = hold[d - 1] + prices[d];
            //@ rest
            rest[d] = Math.max(rest[d - 1], sold[d - 1]);
        //@ -
        }
        //@ done
        return Math.max(sold[n - 1], rest[n - 1]);
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] prices = new int[n];
        for (int i = 0; i < n; i++) prices[i] = Integer.parseInt(tokens.nextToken());
        System.out.println(bestProfit(prices));
    //@ -
    }
}
