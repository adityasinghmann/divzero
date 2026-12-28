import java.io.*;
import java.util.*;

public class Main {
    static List<int[]> threeSum(int[] nums) {
        //@ sort
        Arrays.sort(nums);
        List<int[]> triples = new ArrayList<>();
        int n = nums.length;
        //@ fix-first
        for (int i = 0; i < n - 2; i++) {
            //@ stop-early
            if (nums[i] > 0) break;
            //@ skip-first
            if (i > 0 && nums[i] == nums[i - 1]) continue;
            //@ init
            int left = i + 1, right = n - 1;
            //@ loop
            while (left < right) {
                //@ sum
                int sum = nums[i] + nums[left] + nums[right];
                //@ found
                if (sum == 0) {
                    triples.add(new int[] {nums[i], nums[left], nums[right]});
                    left++;
                    //@ skip-second
                    while (left < right && nums[left] == nums[left - 1]) left++;
                //@ need-more
                } else if (sum < 0) {
                    left++;
                //@ need-less
                } else {
                    right--;
                }
            //@ -
            }
        }
        //@ done
        return triples;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] nums = new int[n];
        for (int i = 0; i < n; i++) nums[i] = Integer.parseInt(tokens.nextToken());
        StringBuilder out = new StringBuilder();
        for (int[] t : threeSum(nums)) {
            out.append(t[0] + " " + t[1] + " " + t[2] + "\n");
        }
        System.out.println(out.length() == 0 ? "EMPTY" : out.toString().trim());
    //@ -
    }
}
