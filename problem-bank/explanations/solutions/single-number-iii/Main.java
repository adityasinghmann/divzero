import java.io.*;
import java.util.*;

public class Main {
    static int[] twoSingles(int[] nums) {
        //@ start
        int both = 0;
        //@ flip
        for (int x : nums) both ^= x;
        //@ split
        int bit = both & -both;
        int one = 0, other = 0;
        //@ groups
        for (int x : nums) {
            if ((x & bit) != 0) one ^= x;
            else other ^= x;
        }
        //@ done
        return new int[]{Math.min(one, other), Math.max(one, other)};
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] nums = new int[n];
        for (int i = 0; i < n; i++) nums[i] = Integer.parseInt(tokens.nextToken());
        int[] pair = twoSingles(nums);
        System.out.println(pair[0] + " " + pair[1]);
    //@ -
    }
}
