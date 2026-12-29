import java.io.*;
import java.util.*;

public class Main {
    static int maximumGap(int[] nums) {
        //@ start
        int n = nums.length;
        int low = Arrays.stream(nums).min().getAsInt();
        int high = Arrays.stream(nums).max().getAsInt();
        if (low == high) return 0;
        //@ width
        int width = Math.max(1, (high - low) / (n - 1));
        int count = (high - low) / width + 1;
        int[] least = new int[count], most = new int[count];
        Arrays.fill(least, Integer.MAX_VALUE);
        Arrays.fill(most, -1);
        for (int x : nums) {
            //@ drop
            int b = (x - low) / width;
            least[b] = Math.min(least[b], x);
            most[b] = Math.max(most[b], x);
        //@ -
        }
        int gap = 0, before = low;
        for (int b = 0; b < count; b++) {
            //@ empty
            if (most[b] < 0) continue;
            //@ gap
            gap = Math.max(gap, least[b] - before);
            before = most[b];
        //@ -
        }
        //@ done
        return gap;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] nums = new int[n];
        for (int i = 0; i < n; i++) nums[i] = Integer.parseInt(tokens.nextToken());
        System.out.println(maximumGap(nums));
    //@ -
    }
}
