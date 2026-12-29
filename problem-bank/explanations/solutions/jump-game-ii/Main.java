import java.io.*;
import java.util.*;

public class Main {
    static int fewestJumps(int[] nums) {
        //@ start
        int jumps = 0, end = 0, far = 0;
        for (int i = 0; i + 1 < nums.length; i++) {
            //@ reach
            far = Math.max(far, i + nums[i]);
            //@ jump
            if (i == end) {
                jumps++;
                end = far;
            }
        //@ -
        }
        //@ done
        return jumps;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] nums = new int[n];
        for (int i = 0; i < n; i++) nums[i] = Integer.parseInt(tokens.nextToken());
        System.out.println(fewestJumps(nums));
    //@ -
    }
}
