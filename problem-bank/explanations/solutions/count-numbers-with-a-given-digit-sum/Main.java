import java.io.*;
import java.util.*;

public class Main {
    static long countNumbers(String n, int s) {
        //@ table
        int m = n.length();
        long[][] free = new long[m][s + 1];
        free[0][0] = 1;
        //@ fill
        for (int k = 1; k < m; k++) {
            for (int t = 0; t <= s; t++) {
                for (int x = 0; x <= Math.min(9, t); x++) {
                    free[k][t] += free[k - 1][t - x];
                }
            }
        }
        //@ digit
        long total = 0;
        int left = s;
        for (int i = 0; i < m; i++) {
            int d = n.charAt(i) - '0', rest = m - 1 - i;
            //@ smaller
            for (int x = 0; x < d && x <= left; x++) {
                total += free[rest][left - x];
            }
            //@ follow
            left -= d;
            if (left < 0) return total;
        //@ -
        }
        //@ done
        return left == 0 ? total + 1 : total;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        String n = in.readLine().trim();
        int s = Integer.parseInt(in.readLine().trim());
        System.out.println(countNumbers(n, s));
    //@ -
    }
}
