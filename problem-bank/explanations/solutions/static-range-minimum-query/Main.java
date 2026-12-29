import java.io.*;
import java.util.*;

public class Main {
    static StreamTokenizer in = new StreamTokenizer(new InputStreamReader(System.in));

    static int next() throws IOException {
        in.nextToken();
        return (int) in.nval;
    }

    static int[] smallest(int[] nums, int[][] queries) {
        //@ start
        int n = nums.length;
        List<int[]> table = new ArrayList<>(List.of(nums));
        int[] out = new int[queries.length];
        //@ double
        for (int half = 1; 2 * half <= n; half *= 2) {
            int[] row = table.get(table.size() - 1);
            int[] next = new int[n - 2 * half + 1];
            for (int i = 0; i < next.length; i++) {
                next[i] = Math.min(row[i], row[i + half]);
            }
            table.add(next);
        }
        for (int q = 0; q < queries.length; q++) {
            int l = queries[q][0], r = queries[q][1];
            //@ level
            int k = 31 - Integer.numberOfLeadingZeros(r - l + 1);
            //@ answer
            int[] row = table.get(k);
            out[q] = Math.min(row[l], row[r - (1 << k) + 1]);
        //@ -
        }
        //@ done
        return out;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        int[] nums = new int[next()];
        for (int i = 0; i < nums.length; i++) nums[i] = next();
        int[][] queries = new int[next()][2];
        for (int[] q : queries) {
            q[0] = next();
            q[1] = next();
        }
        StringBuilder out = new StringBuilder();
        for (int answer : smallest(nums, queries)) out.append(answer).append("\n");
        System.out.print(out);
    //@ -
    }
}
