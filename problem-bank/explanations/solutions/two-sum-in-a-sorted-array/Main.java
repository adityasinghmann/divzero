import java.io.*;
import java.util.*;

public class Main {
    static int[] twoSum(int[] nums, int target) {
        //@ init
        int left = 0, right = nums.length - 1;
        //@ loop
        while (left < right) {
            //@ sum
            long sum = (long) nums[left] + nums[right];
            //@ found
            if (sum == target) {
                return new int[] {left + 1, right + 1};
            //@ need-more
            } else if (sum < target) {
                left++;
            //@ need-less
            } else {
                right--;
            }
        //@ -
        }
        //@ no-pair
        return new int[] {-1, -1};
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
        int[] pair = twoSum(nums, target);
        System.out.println(pair[0] + " " + pair[1]);
    //@ -
    }
}
