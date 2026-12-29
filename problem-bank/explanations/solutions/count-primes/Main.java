import java.io.*;
import java.util.*;

public class Main {
    static int countPrimes(int n) {
        //@ start
        boolean[] prime = new boolean[Math.max(n, 2)];
        Arrays.fill(prime, 2, prime.length, true);
        for (int p = 2; p * p < n; p++) {
            //@ skip
            if (!prime[p]) continue;
            //@ cross
            for (int k = p * p; k < n; k += p) prime[k] = false;
        //@ -
        }
        //@ done
        int count = 0;
        for (boolean yes : prime) {
            if (yes) count++;
        }
        return count;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        System.out.println(countPrimes(n));
    //@ -
    }
}
