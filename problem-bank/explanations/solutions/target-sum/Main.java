import java.io.*;
import java.util.*;

public class Main {
    static long countSigns(int[] nums, int target) {
        //@ goal
        int total = 0;
        for (int x : nums) total += x;
        if (Math.abs(target) > total || (total + target) % 2 != 0) return 0;
        int goal = (total + target) / 2;
        //@ start
        int n = nums.length;
        long[][] ways = new long[n + 1][goal + 1];
        ways[0][0] = 1;
        //@ item
        for (int i = 1; i <= n; i++) {
            int x = nums[i - 1];
            //@ sum
            for (int s = 0; s <= goal; s++) {
                //@ minus
                ways[i][s] = ways[i - 1][s];
                //@ plus
                if (x <= s) {
                    ways[i][s] += ways[i - 1][s - x];
                }
            //@ -
            }
        }
        //@ done
        return ways[n][goal];
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] nums = new int[n];
        for (int i = 0; i < n; i++) nums[i] = Integer.parseInt(tokens.nextToken());
        int target = Integer.parseInt(in.readLine().trim());
        System.out.println(countSigns(nums, target));
    //@ -
    }
}
