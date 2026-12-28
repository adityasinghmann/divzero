import java.io.*;
import java.util.*;

public class Main {
    static long decodings(String digits) {
        //@ start
        int n = digits.length();
        long[] ways = new long[n + 1];
        ways[0] = 1;
        //@ loop
        for (int i = 1; i <= n; i++) {
            //@ one
            if (digits.charAt(i - 1) != '0') {
                ways[i] += ways[i - 1];
            }
            //@ two
            if (i >= 2) {
                int pair = Integer.parseInt(digits.substring(i - 2, i));
                if (10 <= pair && pair <= 26) {
                    ways[i] += ways[i - 2];
                }
            }
        //@ -
        }
        //@ done
        return ways[n];
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        System.out.println(decodings(in.readLine().trim()));
    //@ -
    }
}
