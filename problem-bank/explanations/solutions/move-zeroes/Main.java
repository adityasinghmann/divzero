import java.io.*;
import java.util.*;

public class Main {
    static void moveZeroes(int[] nums) {
        //@ init
        int write = 0;
        //@ scan
        for (int read = 0; read < nums.length; read++) {
            //@ keep
            if (nums[read] != 0) {
                int saved = nums[write];
                nums[write] = nums[read];
                nums[read] = saved;
                write++;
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
        moveZeroes(nums);
        //@ output
        StringBuilder out = new StringBuilder();
        for (int x : nums) out.append(x).append(' ');
        System.out.println(out.toString().trim());
    //@ -
    }
}
