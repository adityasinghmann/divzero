import java.io.*;
import java.util.*;

public class Main {
    static int fewestCoins(int[] coins, int amount) {
        //@ start
        final int IMPOSSIBLE = 1000000000;
        int[] fewest = new int[amount + 1];
        Arrays.fill(fewest, IMPOSSIBLE);
        fewest[0] = 0;
        //@ loop
        for (int a = 1; a <= amount; a++) {
            //@ coin
            for (int coin : coins) {
                //@ try
                if (coin <= a) {
                    fewest[a] = Math.min(fewest[a], fewest[a - coin] + 1);
                }
            //@ -
            }
        }
        //@ done
        return fewest[amount] < IMPOSSIBLE ? fewest[amount] : -1;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] coins = new int[n];
        for (int i = 0; i < n; i++) coins[i] = Integer.parseInt(tokens.nextToken());
        int amount = Integer.parseInt(in.readLine().trim());
        System.out.println(fewestCoins(coins, amount));
    //@ -
    }
}
