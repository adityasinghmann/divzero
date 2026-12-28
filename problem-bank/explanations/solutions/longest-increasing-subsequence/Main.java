import java.io.*;
import java.util.*;

public class Main {
    static int longestIncreasing(int[] nums) {
        //@ start
        int[] tails = new int[nums.length];
        int size = 0;
        //@ loop
        for (int x : nums) {
            //@ find
            int spot = Arrays.binarySearch(tails, 0, size, x);
            if (spot < 0) spot = -(spot + 1);
            //@ extend
            if (spot == size) {
                tails[size++] = x;
            //@ improve
            } else {
                tails[spot] = x;
            }
        //@ -
        }
        //@ done
        return size;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] nums = new int[n];
        for (int i = 0; i < n; i++) nums[i] = Integer.parseInt(tokens.nextToken());
        System.out.println(longestIncreasing(nums));
    //@ -
    }
}
