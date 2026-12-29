import java.io.*;
import java.util.*;

public class Main {
    static int maxCircular(int[] nums) {
        //@ start
        int high = 0, low = 0, total = 0;
        int best = nums[0], worst = nums[0];
        for (int x : nums) {
            //@ high
            high = Math.max(x, high + x);
            best = Math.max(best, high);
            //@ low
            low = Math.min(x, low + x);
            worst = Math.min(worst, low);
            total += x;
        //@ -
        }
        //@ negative
        if (best < 0) return best;
        //@ done
        return Math.max(best, total - worst);
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] nums = new int[n];
        for (int i = 0; i < n; i++) nums[i] = Integer.parseInt(tokens.nextToken());
        System.out.println(maxCircular(nums));
    //@ -
    }
}
