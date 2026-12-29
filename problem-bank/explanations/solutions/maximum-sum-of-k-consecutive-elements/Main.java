import java.io.*;
import java.util.*;

public class Main {
    static long largestSum(int[] nums, int k) {
        //@ first
        long sum = 0;
        for (int i = 0; i < k; i++) sum += nums[i];
        long best = sum;
        for (int i = k; i < nums.length; i++) {
            //@ slide
            sum += nums[i] - nums[i - k];
            //@ record
            best = Math.max(best, sum);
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
        int k = Integer.parseInt(in.readLine().trim());
        System.out.println(largestSum(nums, k));
    //@ -
    }
}
