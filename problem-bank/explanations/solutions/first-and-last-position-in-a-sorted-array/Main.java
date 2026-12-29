import java.io.*;
import java.util.*;

public class Main {
    static int firstAtLeast(int[] nums, int x) {
        //@ start
        int lo = 0, hi = nums.length;
        while (lo < hi) {
            //@ middle
            int mid = (lo + hi) / 2;
            if (nums[mid] < x) lo = mid + 1;
            else hi = mid;
        //@ -
        }
        //@ border
        return lo;
    //@ -
    }

    static int[] positions(int[] nums, int target) {
        //@ first
        int first = firstAtLeast(nums, target);
        //@ missing
        if (first == nums.length || nums[first] != target) return new int[]{-1, -1};
        //@ last
        int last = firstAtLeast(nums, target + 1) - 1;
        return new int[]{first, last};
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
        int[] found = positions(nums, target);
        System.out.println(found[0] + " " + found[1]);
    //@ -
    }
}
