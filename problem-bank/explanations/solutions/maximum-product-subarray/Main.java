import java.io.*;
import java.util.*;

public class Main {
    static int maxProduct(int[] nums) {
        //@ start
        int n = nums.length;
        int[] high = new int[n], low = new int[n];
        high[0] = low[0] = nums[0];
        int best = nums[0];
        //@ loop
        for (int i = 1; i < n; i++) {
            //@ extend
            int x = nums[i];
            int a = high[i - 1] * x;
            int b = low[i - 1] * x;
            //@ keep
            high[i] = Math.max(x, Math.max(a, b));
            low[i] = Math.min(x, Math.min(a, b));
            best = Math.max(best, high[i]);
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
        System.out.println(maxProduct(nums));
    //@ -
    }
}
