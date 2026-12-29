import java.io.*;
import java.util.*;

public class Main {
    static long countSubarrays(int[] nums, int k) {
        //@ start
        Map<Integer, Integer> seen = new HashMap<>();
        seen.put(0, 1);
        int sum = 0;
        long total = 0;
        for (int x : nums) {
            //@ look
            sum += x;
            total += seen.getOrDefault(sum - k, 0);
            //@ add
            seen.merge(sum, 1, Integer::sum);
        //@ -
        }
        //@ done
        return total;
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
        System.out.println(countSubarrays(nums, k));
    //@ -
    }
}
