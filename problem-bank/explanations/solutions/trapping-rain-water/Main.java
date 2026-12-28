import java.io.*;
import java.util.*;

public class Main {
    static long trap(int[] height) {
        //@ init
        int left = 0, right = height.length - 1;
        int leftMax = 0, rightMax = 0;
        long water = 0;
        //@ loop
        while (left < right) {
            //@ left-side
            if (height[left] < height[right]) {
                leftMax = Math.max(leftMax, height[left]);
                water += leftMax - height[left];
                left++;
            //@ right-side
            } else {
                rightMax = Math.max(rightMax, height[right]);
                water += rightMax - height[right];
                right--;
            }
        //@ -
        }
        //@ done
        return water;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] height = new int[n];
        for (int i = 0; i < n; i++) height[i] = Integer.parseInt(tokens.nextToken());
        System.out.println(trap(height));
    //@ -
    }
}
