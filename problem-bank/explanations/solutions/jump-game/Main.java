import java.io.*;
import java.util.*;

public class Main {
    static boolean canReach(int[] nums) {
        //@ start
        int far = 0;
        for (int i = 0; i < nums.length; i++) {
            //@ stuck
            if (i > far) return false;
            //@ reach
            far = Math.max(far, i + nums[i]);
        //@ -
        }
        //@ done
        return true;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] nums = new int[n];
        for (int i = 0; i < n; i++) nums[i] = Integer.parseInt(tokens.nextToken());
        System.out.println(canReach(nums));
    //@ -
    }
}
