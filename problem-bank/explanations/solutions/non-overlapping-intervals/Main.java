import java.io.*;
import java.util.*;

public class Main {
    static StreamTokenizer in = new StreamTokenizer(new InputStreamReader(System.in));

    static int next() throws IOException {
        in.nextToken();
        return (int) in.nval;
    }

    static int fewestRemovals(int[][] intervals) {
        //@ sort
        Arrays.sort(intervals, (a, b) -> Integer.compare(a[1], b[1]));
        int busy = -1, removed = 0;
        for (int[] interval : intervals) {
            int start = interval[0], end = interval[1];
            //@ keep
            if (start >= busy) {
                busy = end;
            //@ remove
            } else {
                removed++;
            }
        //@ -
        }
        //@ done
        return removed;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        int[][] intervals = new int[next()][2];
        for (int[] pair : intervals) {
            pair[0] = next();
            pair[1] = next();
        }
        System.out.println(fewestRemovals(intervals));
    //@ -
    }
}
