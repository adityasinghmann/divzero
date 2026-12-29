import java.io.*;
import java.util.*;

public class Main {
    static int bestProfit(int[] prices) {
        //@ start
        int cheapest = prices[0], best = 0;
        for (int price : prices) {
            //@ sell
            best = Math.max(best, price - cheapest);
            //@ buy
            cheapest = Math.min(cheapest, price);
        //@ -
        }
        //@ done
        return best;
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
