import java.io.*;
import java.util.*;

public class Main {
    static long sortAndCount(int[] nums, int low, int high) {
        //@ small
        if (high - low < 2) return 0;
        //@ halves
        int mid = (low + high) / 2;
        long count = sortAndCount(nums, low, mid) + sortAndCount(nums, mid, high);
        //@ merge
        int[] merged = new int[high - low];
        int i = low, j = mid;
        for (int k = 0; k < merged.length; k++) {
            //@ left
            if (j == high || (i < mid && nums[i] <= nums[j])) {
                merged[k] = nums[i++];
            //@ right
            } else {
                merged[k] = nums[j++];
                count += mid - i;
            }
        //@ -
        }
        //@ back
        System.arraycopy(merged, 0, nums, low, merged.length);
        return count;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] nums = new int[n];
        for (int i = 0; i < n; i++) nums[i] = Integer.parseInt(tokens.nextToken());
        System.out.println(sortAndCount(nums, 0, n));
    //@ -
    }
}
