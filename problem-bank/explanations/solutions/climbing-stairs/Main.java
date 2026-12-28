import java.io.*;
import java.util.*;

public class Main {
    static long climb(int n) {
        //@ start
        long[] ways = new long[n + 1];
        ways[0] = 1;
        ways[1] = 1;
        //@ loop
        for (int i = 2; i <= n; i++) {
            //@ fill
            ways[i] = ways[i - 1] + ways[i - 2];
        //@ -
        }
        //@ done
        return ways[n];
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        System.out.println(climb(Integer.parseInt(in.readLine().trim())));
    //@ -
    }
}
