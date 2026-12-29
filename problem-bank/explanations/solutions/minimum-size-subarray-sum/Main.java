import java.io.*;
import java.util.*;

public class Main {
    static int shortest(int[] nums, int target) {
        //@ start
        int left = 0, sum = 0;
        int best = nums.length + 1;
        for (int right = 0; right < nums.length; right++) {
            //@ enter
            sum += nums[right];
            while (sum >= target) {
                //@ shrink
                best = Math.min(best, right - left + 1);
                sum -= nums[left];
                left++;
            //@ -
            }
        }
        //@ done
        return best > nums.length ? 0 : best;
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
        System.out.println(shortest(nums, target));
    //@ -
    }
}
