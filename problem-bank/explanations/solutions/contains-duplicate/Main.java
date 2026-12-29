import java.io.*;
import java.util.*;

public class Main {
    static boolean hasDuplicate(int[] nums) {
        //@ start
        Set<Integer> seen = new HashSet<>();
        for (int x : nums) {
            //@ check
            if (seen.contains(x)) return true;
            //@ add
            seen.add(x);
        //@ -
        }
        //@ done
        return false;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] nums = new int[n];
        for (int i = 0; i < n; i++) nums[i] = Integer.parseInt(tokens.nextToken());
        System.out.println(hasDuplicate(nums));
    //@ -
    }
}
