import java.io.*;
import java.util.*;

public class Main {
    static boolean firstCanWin(int[] nums) {
        //@ single
        int n = nums.length;
        int[][] lead = new int[n][n];
        for (int i = 0; i < n; i++) lead[i][i] = nums[i];
        //@ cells
        for (int l = n - 1; l >= 0; l--) {
            for (int r = l + 1; r < n; r++) {
                //@ choose
                int takeLeft = nums[l] - lead[l + 1][r];
                int takeRight = nums[r] - lead[l][r - 1];
                lead[l][r] = Math.max(takeLeft, takeRight);
            //@ -
            }
        }
        //@ done
        return lead[0][n - 1] >= 0;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] nums = new int[n];
        for (int i = 0; i < n; i++) nums[i] = Integer.parseInt(tokens.nextToken());
        System.out.println(firstCanWin(nums));
    //@ -
    }
}
