import java.io.*;
import java.util.*;

public class Main {
    static int mostCoins(int[] nums) {
        //@ border
        int n = nums.length + 2;
        int[] a = new int[n];
        a[0] = a[n - 1] = 1;
        System.arraycopy(nums, 0, a, 1, nums.length);
        int[][] best = new int[n][n];
        //@ gap
        for (int width = 2; width < n; width++) {
            for (int l = 0; l + width < n; l++) {
                int r = l + width;
                //@ last
                for (int k = l + 1; k < r; k++) {
                    int coins = best[l][k] + a[l] * a[k] * a[r] + best[k][r];
                    best[l][r] = Math.max(best[l][r], coins);
                }
            //@ -
            }
        }
        //@ done
        return best[0][n - 1];
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] nums = new int[n];
        for (int i = 0; i < n; i++) nums[i] = Integer.parseInt(tokens.nextToken());
        System.out.println(mostCoins(nums));
    //@ -
    }
}
