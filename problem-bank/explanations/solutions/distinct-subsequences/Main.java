import java.io.*;
import java.util.*;

public class Main {
    static int countSpellings(String s, String t) {
        //@ table
        final int MOD = 1000000007;
        int n = s.length(), m = t.length();
        int[][] ways = new int[n + 1][m + 1];
        for (int i = 0; i <= n; i++) ways[i][0] = 1;
        //@ cells
        for (int i = 1; i <= n; i++) {
            for (int j = 1; j <= m; j++) {
                //@ skip
                ways[i][j] = ways[i - 1][j];
                //@ use
                if (s.charAt(i - 1) == t.charAt(j - 1)) {
                    ways[i][j] = (ways[i][j] + ways[i - 1][j - 1]) % MOD;
                }
            //@ -
            }
        }
        //@ done
        return ways[n][m];
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        String s = in.readLine().trim(), t = in.readLine().trim();
        System.out.println(countSpellings(s, t));
    //@ -
    }
}
