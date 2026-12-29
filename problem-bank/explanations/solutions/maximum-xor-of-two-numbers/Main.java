import java.io.*;
import java.util.*;

public class Main {
    static int largestXor(int[] nums) {
        //@ start
        int bits = 0;
        while (Arrays.stream(nums).max().getAsInt() >> bits != 0) bits++;
        // The children of a node are at 2 * node and 2 * node + 1.
        int[] next = new int[2 * (nums.length * bits + 1)];
        int nodes = 1;
        for (int x : nums) {
            int node = 0;
            for (int k = bits - 1; k >= 0; k--) {
                //@ insert
                int bit = x >> k & 1;
                if (next[2 * node + bit] == 0) next[2 * node + bit] = nodes++;
                node = next[2 * node + bit];
            //@ -
            }
        }
        int best = 0;
        for (int x : nums) {
            //@ begin
            int node = 0, result = 0;
            for (int k = bits - 1; k >= 0; k--) {
                //@ wish
                int bit = x >> k & 1;
                if (next[2 * node + 1 - bit] != 0) {
                    node = next[2 * node + 1 - bit];
                    result += 1 << k;
                //@ settle
                } else {
                    node = next[2 * node + bit];
                }
            //@ -
            }
            //@ record
            best = Math.max(best, result);
        //@ -
        }
        //@ done
        return best;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] nums = new int[n];
        for (int i = 0; i < n; i++) nums[i] = Integer.parseInt(tokens.nextToken());
        System.out.println(largestXor(nums));
    //@ -
    }
}
