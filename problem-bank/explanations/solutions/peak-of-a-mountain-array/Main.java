import java.io.*;
import java.util.*;

public class Main {
    static int peak(int[] nums) {
        //@ start
        int lo = 0, hi = nums.length - 1;
        while (lo < hi) {
            //@ middle
            int mid = (lo + hi) / 2;
            //@ cut
            if (nums[mid] < nums[mid + 1]) lo = mid + 1;
            else hi = mid;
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
        System.out.println(peak(nums));
    //@ -
    }
}
