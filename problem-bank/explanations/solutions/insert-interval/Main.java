import java.io.*;
import java.util.*;

public class Main {
    static StreamTokenizer in = new StreamTokenizer(new InputStreamReader(System.in));

    static int next() throws IOException {
        in.nextToken();
        return (int) in.nval;
    }

    static List<int[]> insert(int[][] intervals, int s, int e) {
        //@ start
        List<int[]> out = new ArrayList<>();
        int i = 0, n = intervals.length;
        //@ before
        while (i < n && intervals[i][1] < s) out.add(intervals[i++]);
        //@ join
        while (i < n && intervals[i][0] <= e) {
            s = Math.min(s, intervals[i][0]);
            e = Math.max(e, intervals[i][1]);
            i++;
        }
        //@ place
        out.add(new int[]{s, e});
        //@ after
        while (i < n) out.add(intervals[i++]);
        //@ done
        return out;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        int[][] intervals = new int[next()][2];
        for (int[] pair : intervals) {
            pair[0] = next();
            pair[1] = next();
        }
        StringBuilder out = new StringBuilder();
        for (int[] pair : insert(intervals, next(), next())) {
            out.append(pair[0]).append(" ").append(pair[1]).append("\n");
        }
        System.out.print(out);
    //@ -
    }
}
