import java.io.*;
import java.util.*;

public class Main {
    static int editDistance(String a, String b) {
        //@ table
        int n = a.length(), m = b.length();
        int[][] edits = new int[n + 1][m + 1];
        for (int i = 0; i <= n; i++) edits[i][0] = i;
        for (int j = 0; j <= m; j++) edits[0][j] = j;
        //@ cells
        for (int i = 1; i <= n; i++) {
            for (int j = 1; j <= m; j++) {
                //@ same
                if (a.charAt(i - 1) == b.charAt(j - 1)) {
                    edits[i][j] = edits[i - 1][j - 1];
                //@ differ
                } else {
                    int replace = edits[i - 1][j - 1];
                    int remove = edits[i - 1][j];
                    int insert = edits[i][j - 1];
                    edits[i][j] = 1 + Math.min(replace, Math.min(remove, insert));
                }
            //@ -
            }
        }
        //@ done
        return edits[n][m];
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        String a = in.readLine().trim(), b = in.readLine().trim();
        System.out.println(editDistance(a, b));
    //@ -
    }
}
