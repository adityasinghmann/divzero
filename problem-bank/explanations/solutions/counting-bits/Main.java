import java.io.*;
import java.util.*;

public class Main {
    static int[] countBits(int n) {
        //@ start
        int[] ones = new int[n + 1];
        //@ count
        for (int i = 1; i <= n; i++) ones[i] = ones[i / 2] + i % 2;
        //@ done
        return ones;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringBuilder out = new StringBuilder();
        for (int x : countBits(n)) out.append(x).append(" ");
        System.out.println(out);
    //@ -
    }
}
