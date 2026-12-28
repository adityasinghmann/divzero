import java.io.*;
import java.util.*;

public class Main {
    static boolean matches(String s, String pattern) {
        //@ table
        int n = s.length(), m = pattern.length();
        boolean[][] ok = new boolean[n + 1][m + 1];
        ok[0][0] = true;
        //@ cells
        for (int i = 0; i <= n; i++) {
            for (int j = 1; j <= m; j++) {
                char p = pattern.charAt(j - 1);
                //@ star
                if (p == '*') {
                    char x = pattern.charAt(j - 2);
                    boolean fits = i > 0 && (x == '.' || x == s.charAt(i - 1));
                    boolean more = fits && ok[i - 1][j];
                    ok[i][j] = ok[i][j - 2] || more;
                //@ single
                } else {
                    boolean fits = i > 0 && (p == '.' || p == s.charAt(i - 1));
                    ok[i][j] = fits && ok[i - 1][j - 1];
                }
            //@ -
            }
        }
        //@ done
        return ok[n][m];
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        String s = in.readLine().trim(), pattern = in.readLine().trim();
        System.out.println(matches(s, pattern));
    //@ -
    }
}
