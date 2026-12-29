import java.io.*;
import java.util.*;

public class Main {
    static void nextPermutation(int[] nums) {
        //@ dip
        int i = nums.length - 2;
        while (i >= 0 && nums[i] >= nums[i + 1]) i--;
        //@ partner
        if (i >= 0) {
            int j = nums.length - 1;
            while (nums[j] <= nums[i]) j--;
            //@ swap
            swap(nums, i, j);
        }
        //@ tail
        for (int a = i + 1, b = nums.length - 1; a < b; a++, b--) swap(nums, a, b);
    //@ -
    }

    static void swap(int[] nums, int a, int b) {
        int value = nums[a];
        nums[a] = nums[b];
        nums[b] = value;
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] nums = new int[n];
        for (int i = 0; i < n; i++) nums[i] = Integer.parseInt(tokens.nextToken());
        nextPermutation(nums);
        StringBuilder out = new StringBuilder();
        for (int x : nums) out.append(x).append(" ");
        System.out.println(out);
    //@ -
    }
}
