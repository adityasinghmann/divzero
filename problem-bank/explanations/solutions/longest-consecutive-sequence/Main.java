import java.io.*;
import java.util.*;

public class Main {
    static int longestRun(int[] nums) {
        //@ start
        Set<Integer> numbers = new HashSet<>();
        for (int x : nums) numbers.add(x);
        int best = 0;
        for (int x : numbers) {
            //@ skip
            if (numbers.contains(x - 1)) continue;
            //@ count
            int end = x + 1;
            while (numbers.contains(end)) end++;
            //@ best
            best = Math.max(best, end - x);
        //@ -
        }
        //@ done
        return best;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] nums = new int[n];
        for (int i = 0; i < n; i++) nums[i] = Integer.parseInt(tokens.nextToken());
        System.out.println(longestRun(nums));
    //@ -
    }
}
