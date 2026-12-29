import java.io.*;
import java.util.*;

public class Main {
    static double median(int[] a, int[] b) {
        //@ start
        if (a.length > b.length) return median(b, a);
        int n = a.length, m = b.length;
        int half = (n + m + 1) / 2;
        int lo = 0, hi = n;
        while (true) {
            //@ cut
            int i = (lo + hi) / 2;
            int j = half - i;
            //@ borders
            int aLeft = i > 0 ? a[i - 1] : Integer.MIN_VALUE;
            int aRight = i < n ? a[i] : Integer.MAX_VALUE;
            int bLeft = j > 0 ? b[j - 1] : Integer.MIN_VALUE;
            int bRight = j < m ? b[j] : Integer.MAX_VALUE;
            //@ move
            if (aLeft > bRight) {
                hi = i - 1;
            } else if (bLeft > aRight) {
                lo = i + 1;
            } else {
                //@ done
                int low = Math.max(aLeft, bLeft);
                if ((n + m) % 2 == 1) return low;
                return (low + Math.min(aRight, bRight)) / 2.0;
            }
        //@ -
        }
    }

    //@ io
    static int[] readArray(BufferedReader in) throws IOException {
        int[] values = new int[Integer.parseInt(in.readLine().trim())];
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        for (int i = 0; i < values.length; i++) {
            values[i] = Integer.parseInt(tokens.nextToken());
        }
        return values;
    }
    //@ -

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int[] a = readArray(in), b = readArray(in);
        System.out.println(median(a, b));
    //@ -
    }
}
