import java.io.*;
import java.util.*;

public class Main {
    static List<Double> medians(int[] nums) {
        //@ start
        PriorityQueue<Integer> low = new PriorityQueue<>(Comparator.reverseOrder());
        PriorityQueue<Integer> high = new PriorityQueue<>();
        List<Double> out = new ArrayList<>();
        for (int x : nums) {
            //@ sort
            low.add(x);
            high.add(low.poll());
            //@ balance
            if (high.size() > low.size()) low.add(high.poll());
            //@ median
            boolean odd = low.size() > high.size();
            out.add(odd ? low.peek() : (low.peek() + high.peek()) / 2.0);
        //@ -
        }
        //@ done
        return out;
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
        for (double x : medians(nums)) out.append(x).append("\n");
        System.out.print(out);
    //@ -
    }
}
