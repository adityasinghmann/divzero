import java.io.*;
import java.util.*;

public class Main {
    static StreamTokenizer in = new StreamTokenizer(new InputStreamReader(System.in));

    static int next() throws IOException {
        in.nextToken();
        return (int) in.nval;
    }

    static final long MOD = 1_000_000_007;

    static long power(long base, long exp) {
        //@ power
        long result = 1;
        for (; exp > 0; exp /= 2) {
            if (exp % 2 == 1) result = result * base % MOD;
            base = base * base % MOD;
        }
        return result;
    //@ -
    }

    static long[] choose(int[][] queries) {
        //@ start
        int most = 0;
        for (int[] q : queries) most = Math.max(most, q[0]);
        long[] fact = new long[most + 1], undo = new long[most + 1];
        long[] out = new long[queries.length];
        fact[0] = 1;
        //@ factorials
        for (int i = 1; i <= most; i++) fact[i] = fact[i - 1] * i % MOD;
        //@ inverse
        undo[most] = power(fact[most], MOD - 2);
        //@ backwards
        for (int i = most; i > 0; i--) undo[i - 1] = undo[i] * i % MOD;
        for (int q = 0; q < queries.length; q++) {
            //@ query
            int n = queries[q][0], k = queries[q][1];
            if (k > n) out[q] = 0;
            else out[q] = fact[n] * undo[k] % MOD * undo[n - k] % MOD;
        //@ -
        }
        //@ done
        return out;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        int[][] queries = new int[next()][2];
        for (int[] q : queries) {
            q[0] = next();
            q[1] = next();
        }
        StringBuilder out = new StringBuilder();
        for (long answer : choose(queries)) out.append(answer).append("\n");
        System.out.print(out);
    //@ -
    }
}
