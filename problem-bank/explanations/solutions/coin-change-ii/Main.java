import java.io.*;
import java.util.*;

public class Main {
    static long combinations(int amount, int[] coins) {
        //@ start
        int n = coins.length;
        long[][] ways = new long[n + 1][amount + 1];
        ways[0][0] = 1;
        //@ coin
        for (int i = 1; i <= n; i++) {
            int coin = coins[i - 1];
            //@ amount
            for (int a = 0; a <= amount; a++) {
                //@ without
                ways[i][a] = ways[i - 1][a];
                //@ with
                if (coin <= a) {
                    ways[i][a] += ways[i][a - coin];
                }
            //@ -
            }
        }
        //@ done
        return ways[n][amount];
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int amount = Integer.parseInt(in.readLine().trim());
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] coins = new int[n];
        for (int i = 0; i < n; i++) coins[i] = Integer.parseInt(tokens.nextToken());
        System.out.println(combinations(amount, coins));
    //@ -
    }
}
