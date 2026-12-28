import java.io.*;
import java.util.*;

public class Main {
    static void swap(int[] nums, int i, int j) {
        int saved = nums[i];
        nums[i] = nums[j];
        nums[j] = saved;
    }

    static void sortColors(int[] nums) {
        //@ init
        int low = 0, mid = 0, high = nums.length - 1;
        //@ loop
        while (mid <= high) {
            //@ zero
            if (nums[mid] == 0) {
                swap(nums, low, mid);
                low++;
                mid++;
            //@ one
            } else if (nums[mid] == 1) {
                mid++;
            //@ two
            } else {
                swap(nums, mid, high);
                high--;
            }
        //@ -
        }
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] nums = new int[n];
        for (int i = 0; i < n; i++) nums[i] = Integer.parseInt(tokens.nextToken());
        sortColors(nums);
        //@ output
        StringBuilder out = new StringBuilder();
        for (int x : nums) out.append(x).append(' ');
        System.out.println(out.toString().trim());
    //@ -
    }
}
