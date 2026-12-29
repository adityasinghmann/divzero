import java.io.*;
import java.util.*;

public class Main {
    static long[] productExceptSelf(int[] nums) {
        //@ start
        int n = nums.length;
        long[] out = new long[n];
        long before = 1, after = 1;
        //@ left
        for (int i = 0; i < n; i++) {
            out[i] = before;
            before *= nums[i];
        }
        //@ right
        for (int i = n - 1; i >= 0; i--) {
            out[i] *= after;
            after *= nums[i];
        }
        //@ done
        return out;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] nums = new int[n];
        for (int i = 0; i < n; i++) nums[i] = Integer.parseInt(tokens.nextToken());
        StringBuilder out = new StringBuilder();
        for (long x : productExceptSelf(nums)) out.append(x).append(" ");
        System.out.println(out);
    //@ -
    }
}
