import java.io.*;
import java.util.*;

public class Main {
    static long atMost(int[] nums, int k) {
        //@ start
        int[] count = new int[nums.length + 1];
        int left = 0, different = 0;
        long pieces = 0;
        for (int right = 0; right < nums.length; right++) {
            //@ enter
            if (count[nums[right]]++ == 0) different++;
            while (different > k) {
                //@ shrink
                if (--count[nums[left]] == 0) different--;
                left++;
            //@ -
            }
            //@ add
            pieces += right - left + 1;
        //@ -
        }
        //@ total
        return pieces;
    //@ -
    }

    static long exactly(int[] nums, int k) {
        //@ both
        long most = atMost(nums, k);
        long fewer = atMost(nums, k - 1);
        //@ subtract
        return most - fewer;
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
        System.out.println(exactly(nums, k));
    //@ -
    }
}
