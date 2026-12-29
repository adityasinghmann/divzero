import java.io.*;
import java.util.*;

public class Main {
    static int sumOfTotals(int[] nums) {
        //@ start
        int seen = 0;
        //@ collect
        for (int x : nums) seen |= x;
        //@ done
        return seen << (nums.length - 1);
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] nums = new int[n];
        for (int i = 0; i < n; i++) nums[i] = Integer.parseInt(tokens.nextToken());
        System.out.println(sumOfTotals(nums));
    //@ -
    }
}
