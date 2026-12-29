import java.io.*;
import java.util.*;

public class Main {
    static StreamTokenizer in = new StreamTokenizer(new InputStreamReader(System.in));

    static int next() throws IOException {
        in.nextToken();
        return (int) in.nval;
    }

    static int[] finalArray(int n, int[][] updates) {
        //@ start
        int[] change = new int[n + 1];
        //@ mark
        for (int[] update : updates) {
            int left = update[0], right = update[1], value = update[2];
            change[left] += value;
            change[right + 1] -= value;
        }
        //@ add
        int[] out = new int[n];
        int height = 0;
        for (int i = 0; i < n; i++) {
            height += change[i];
            out[i] = height;
        }
        //@ done
        return out;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        int n = next(), m = next();
        int[][] updates = new int[m][3];
        for (int[] update : updates) {
            for (int k = 0; k < 3; k++) update[k] = next();
        }
        StringBuilder out = new StringBuilder();
        for (int x : finalArray(n, updates)) out.append(x).append(" ");
        System.out.println(out);
    //@ -
    }
}
