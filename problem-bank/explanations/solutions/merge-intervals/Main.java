import java.io.*;
import java.util.*;

public class Main {
    static StreamTokenizer in = new StreamTokenizer(new InputStreamReader(System.in));

    static int next() throws IOException {
        in.nextToken();
        return (int) in.nval;
    }

    static List<int[]> merge(int[][] intervals) {
        //@ sort
        Arrays.sort(intervals, (a, b) -> Integer.compare(a[0], b[0]));
        List<int[]> out = new ArrayList<>();
        for (int[] interval : intervals) {
            int start = interval[0], end = interval[1];
            //@ join
            if (!out.isEmpty() && start <= out.get(out.size() - 1)[1]) {
                int[] previous = out.get(out.size() - 1);
                previous[1] = Math.max(previous[1], end);
            //@ new
            } else {
                out.add(new int[]{start, end});
            }
        //@ -
        }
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
        for (int[] pair : merge(intervals)) {
            out.append(pair[0]).append(" ").append(pair[1]).append("\n");
        }
        System.out.print(out);
    //@ -
    }
}
