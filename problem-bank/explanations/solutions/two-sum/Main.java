import java.io.*;
import java.util.*;

public class Main {
    static int[] twoSum(int[] nums, int target) {
        //@ start
        Map<Integer, Integer> place = new HashMap<>();
        for (int j = 0; j < nums.length; j++) {
            //@ check
            Integer i = place.get(target - nums[j]);
            if (i != null) return new int[] {i, j};
            //@ add
            place.put(nums[j], j);
        //@ -
        }
        //@ never
        return new int[] {-1, -1};
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] nums = new int[n];
        for (int i = 0; i < n; i++) nums[i] = Integer.parseInt(tokens.nextToken());
        int target = Integer.parseInt(in.readLine().trim());
        int[] pair = twoSum(nums, target);
        System.out.println(pair[0] + " " + pair[1]);
    //@ -
    }
}
