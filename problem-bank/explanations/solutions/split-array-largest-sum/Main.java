import java.io.*;
import java.util.*;

public class Main {
    static int partsNeeded(int[] nums, long limit) {
        //@ fill
        int parts = 1;
        long sum = 0;
        for (int x : nums) {
            if (sum + x > limit) {
                parts++;
                sum = 0;
            }
            sum += x;
        }
        return parts;
    //@ -
    }

    static long smallestLimit(int[] nums, int k) {
        //@ start
        long lo = Arrays.stream(nums).max().getAsInt();
        long hi = Arrays.stream(nums).asLongStream().sum();
        while (lo < hi) {
            //@ middle
            long mid = (lo + hi) / 2;
            int parts = partsNeeded(nums, mid);
            //@ cut
            if (parts <= k) hi = mid;
            else lo = mid + 1;
        //@ -
        }
        //@ done
        return lo;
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
        System.out.println(smallestLimit(nums, k));
    //@ -
    }
}
