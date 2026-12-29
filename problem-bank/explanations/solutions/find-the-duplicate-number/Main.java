import java.io.*;
import java.util.*;

public class Main {
    static int duplicate(int[] nums) {
        //@ start
        int slow = 0, fast = 0;
        while (true) {
            //@ run
            slow = nums[slow];
            fast = nums[nums[fast]];
            //@ meet
            if (slow == fast) break;
        //@ -
        }
        //@ again
        int finder = 0;
        while (finder != slow) {
            //@ walk
            finder = nums[finder];
            slow = nums[slow];
        //@ -
        }
        //@ found
        return finder;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] nums = new int[n];
        for (int i = 0; i < n; i++) nums[i] = Integer.parseInt(tokens.nextToken());
        System.out.println(duplicate(nums));
    //@ -
    }
}
