import java.io.*;
import java.util.*;

public class Main {
    static int longestPalindrome(String s) {
        //@ table
        int n = s.length();
        int[][] keep = new int[n][n];
        for (int i = 0; i < n; i++) keep[i][i] = 1;
        //@ cells
        for (int l = n - 1; l >= 0; l--) {
            for (int r = l + 1; r < n; r++) {
                //@ same
                if (s.charAt(l) == s.charAt(r)) {
                    keep[l][r] = keep[l + 1][r - 1] + 2;
                //@ differ
                } else {
                    keep[l][r] = Math.max(keep[l + 1][r], keep[l][r - 1]);
                }
            //@ -
            }
        }
        //@ done
        return keep[0][n - 1];
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        System.out.println(longestPalindrome(in.readLine().trim()));
    //@ -
    }
}
