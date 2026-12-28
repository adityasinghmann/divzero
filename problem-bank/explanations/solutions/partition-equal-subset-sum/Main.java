import java.io.*;
import java.util.*;

public class Main {
    static boolean canSplit(int[] nums) {
        //@ half
        int total = 0;
        for (int x : nums) total += x;
        if (total % 2 == 1) return false;
        int half = total / 2;
        //@ start
        int n = nums.length;
        boolean[][] can = new boolean[n + 1][half + 1];
        can[0][0] = true;
        //@ item
        for (int i = 1; i <= n; i++) {
            int x = nums[i - 1];
            //@ sum
            for (int s = 0; s <= half; s++) {
                //@ leave
                can[i][s] = can[i - 1][s];
                //@ take
                if (x <= s && can[i - 1][s - x]) {
                    can[i][s] = true;
                }
            //@ -
            }
        }
        //@ done
        return can[n][half];
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] nums = new int[n];
        for (int i = 0; i < n; i++) nums[i] = Integer.parseInt(tokens.nextToken());
        System.out.println(canSplit(nums));
    //@ -
    }
}
