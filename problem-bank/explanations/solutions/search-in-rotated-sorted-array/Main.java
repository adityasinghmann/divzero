import java.io.*;
import java.util.*;

public class Main {
    static int search(int[] nums, int target) {
        //@ start
        int lo = 0, hi = nums.length - 1;
        while (lo <= hi) {
            //@ middle
            int mid = (lo + hi) / 2;
            if (nums[mid] == target) return mid;
            //@ side
            if (nums[lo] <= nums[mid]) {
                //@ left
                if (nums[lo] <= target && target < nums[mid]) hi = mid - 1;
                else lo = mid + 1;
            //@ right
            } else {
                if (nums[mid] < target && target <= nums[hi]) lo = mid + 1;
                else hi = mid - 1;
            }
        //@ -
        }
        //@ done
        return -1;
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
        System.out.println(search(nums, target));
    //@ -
    }
}
