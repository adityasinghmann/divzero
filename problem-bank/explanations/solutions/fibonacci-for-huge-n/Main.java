import java.io.*;
import java.util.*;

public class Main {
    static final long MOD = 1_000_000_007;

    static long[][] times(long[][] a, long[][] b) {
        //@ times
        long[][] out = new long[2][2];
        for (int r = 0; r < 2; r++) {
            for (int c = 0; c < 2; c++) {
                out[r][c] = (a[r][0] * b[0][c] + a[r][1] * b[1][c]) % MOD;
            }
        }
        return out;
    //@ -
    }

    static long fibonacci(long n) {
        //@ start
        long[][] result = {{1, 0}, {0, 1}};
        long[][] step = {{1, 1}, {1, 0}};
        while (n > 0) {
            //@ use
            if (n % 2 == 1) result = times(result, step);
            //@ square
            step = times(step, step);
            n /= 2;
        //@ -
        }
        //@ done
        return result[0][1];
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        System.out.println(fibonacci(Long.parseLong(in.readLine().trim())));
    //@ -
    }
}
