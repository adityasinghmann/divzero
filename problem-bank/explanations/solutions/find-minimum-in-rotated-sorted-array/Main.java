import java.io.*;
import java.util.*;

public class Main {
    static int smallest(int[] nums) {
        //@ start
        int lo = 0, hi = nums.length - 1;
        while (lo < hi) {
            //@ middle
            int mid = (lo + hi) / 2;
            //@ cut
            if (nums[mid] > nums[hi]) lo = mid + 1;
            else hi = mid;
        //@ -
        }
        //@ done
        return nums[lo];
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] nums = new int[n];
        for (int i = 0; i < n; i++) nums[i] = Integer.parseInt(tokens.nextToken());
        System.out.println(smallest(nums));
    //@ -
    }
}
